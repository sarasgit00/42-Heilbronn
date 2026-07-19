/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   release.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: sabo-gla <sabo-gla@student.42.fr>          #+#  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026-07-02 00:41:22 by sabo-gla          #+#    #+#             */
/*   Updated: 2026-07-02 00:41:22 by sabo-gla         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <unistd.h>

void	free_usb(t_usb *d, t_env *env)
{
	pthread_mutex_lock(&d->lock);
	d->owner_index = 0;
	d->cooldown_until = current_time_ms() + env->config.cooldown_limit;
	pthread_cond_broadcast(&d->cond);
	pthread_mutex_unlock(&d->lock);
}

int	run_debugging(t_dev *self)
{
	t_env	*env;

	env = self->env;
	pthread_mutex_lock(&env->lock_state);
	if (env->sim_ended)
	{
		pthread_mutex_unlock(&env->lock_state);
		return (0);
	}
	self->status = STATE_DEBUGGING;
	pthread_mutex_unlock(&env->lock_state);
	output_state(env, current_time_ms(), self->index, "is debugging");
	usleep(env->config.debug_duration * 1000);
	return (1);
}

int	run_refactoring(t_dev *self)
{
	t_env	*env;

	env = self->env;
	pthread_mutex_lock(&env->lock_state);
	if (env->sim_ended)
	{
		pthread_mutex_unlock(&env->lock_state);
		return (0);
	}
	self->status = STATE_REFACTORING;
	pthread_mutex_unlock(&env->lock_state);
	output_state(env, current_time_ms(), self->index, "is refactoring");
	usleep(env->config.refactor_duration * 1000);
	return (1);
}
