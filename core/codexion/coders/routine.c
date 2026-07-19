/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   routine.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: sabo-gla <sabo-gla@student.42.fr>          #+#  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026-07-06 01:55:17 by sabo-gla          #+#    #+#             */
/*   Updated: 2026-07-06 01:55:17 by sabo-gla         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <unistd.h>

static int	get_usbs(t_dev *self, t_usb **first, t_usb **second)
{
	t_env	*env;

	env = self->env;
	*first = self->usb_l;
	*second = self->usb_r;
	if ((*first)->index > (*second)->index)
	{
		*first = self->usb_r;
		*second = self->usb_l;
	}
	if (!grab_usb(*first, self->index, env))
		return (0);
	output_state(env, current_time_ms(), self->index, "has taken a dongle");
	if (!grab_usb(*second, self->index, env))
	{
		free_usb(*first, env);
		return (0);
	}
	output_state(env, current_time_ms(), self->index, "has taken a dongle");
	return (1);
}

static int	compile_phase(t_dev *self, t_usb *first, t_usb *second)
{
	t_env		*env;
	long long	now;

	env = self->env;
	pthread_mutex_lock(&env->lock_state);
	if (env->sim_ended)
	{
		pthread_mutex_unlock(&env->lock_state);
		free_usb(first, env);
		free_usb(second, env);
		return (0);
	}
	self->status = STATE_COMPILING;
	now = current_time_ms();
	self->compile_start = now;
	self->expiry = now + env->config.burn_limit;
	pthread_cond_broadcast(&env->cond_monitor);
	pthread_mutex_unlock(&env->lock_state);
	output_state(env, now, self->index, "is compiling");
	usleep(env->config.run_duration * 1000);
	free_usb(first, env);
	free_usb(second, env);
	return (1);
}

static int	check_simulation_finished(t_env *env)
{
	int	all_done;
	int	i;

	all_done = 1;
	i = 0;
	while (i < env->config.devs_count)
	{
		if (env->dev_list[i].count < env->config.compiles_target)
		{
			all_done = 0;
			break ;
		}
		i++;
	}
	if (all_done)
	{
		env->sim_ended = 1;
		pthread_cond_broadcast(&env->cond_monitor);
		i = -1;
		while (++i < env->config.devs_count)
			pthread_cond_broadcast(&env->usb_list[i].cond);
		return (1);
	}
	return (0);
}

static int	check_all_done(t_dev *self)
{
	t_env	*env;
	int		finished;

	env = self->env;
	pthread_mutex_lock(&env->lock_state);
	if (env->sim_ended)
	{
		pthread_mutex_unlock(&env->lock_state);
		return (0);
	}
	self->count++;
	finished = check_simulation_finished(env);
	pthread_mutex_unlock(&env->lock_state);
	return (!finished);
}

void	*dev_run(void *arg)
{
	t_dev	*self;
	t_usb	*first;
	t_usb	*second;

	self = (t_dev *)arg;
	if (self->index % 2 == 0)
		usleep(1000);
	while (1)
	{
		pthread_mutex_lock(&self->env->lock_state);
		if (self->env->sim_ended)
		{
			pthread_mutex_unlock(&self->env->lock_state);
			break ;
		}
		self->status = STATE_WAITING;
		pthread_mutex_unlock(&self->env->lock_state);
		if (!get_usbs(self, &first, &second)
			|| !compile_phase(self, first, second)
			|| !check_all_done(self) || !run_debugging(self)
			|| !run_refactoring(self))
			break ;
	}
	return (NULL);
}
