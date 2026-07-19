/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: sabo-gla <sabo-gla@student.42.fr>          #+#  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026-07-01 00:27:40 by sabo-gla          #+#    #+#             */
/*   Updated: 2026-07-01 00:27:40 by sabo-gla         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void	destroy_env(t_env *env)
{
	int	i;

	i = 0;
	pthread_mutex_destroy(&env->lock_state);
	pthread_mutex_destroy(&env->lock_print);
	pthread_cond_destroy(&env->cond_monitor);
	while (i < env->config.devs_count)
	{
		pthread_mutex_destroy(&env->usb_list[i].lock);
		pthread_cond_destroy(&env->usb_list[i].cond);
		i++;
	}
	free(env->dev_list);
	free(env->usb_list);
}

static void	start_simulation(t_env *env, pthread_t *monitor_thread)
{
	int	i;

	i = 0;
	pthread_create(monitor_thread, NULL, monitor_run, env);
	while (i < env->config.devs_count)
	{
		pthread_create(&env->dev_list[i].th, NULL, dev_run, &env->dev_list[i]);
		i++;
	}
}

int	main(int ac, char **av)
{
	t_env		env;
	pthread_t	monitor_thread;
	int			i;

	i = 0;
	memset(&env, 0, sizeof(t_env));
	if (!parse_inputs(ac, av, &env.config))
	{
		fprintf(stderr, "Error: Invalid arguments.\n");
		return (1);
	}
	env.config.init_time = current_time_ms();
	if (!setup_environment(&env))
		return (1);
	start_simulation(&env, &monitor_thread);
	pthread_join(monitor_thread, NULL);
	while (i < env.config.devs_count)
	{
		pthread_join(env.dev_list[i].th, NULL);
		i++;
	}
	destroy_env(&env);
	return (0);
}
