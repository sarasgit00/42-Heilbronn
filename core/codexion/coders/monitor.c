/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   monitor.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: sabo-gla <sabo-gla@student.42.fr>          #+#  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026-07-06 01:47:52 by sabo-gla          #+#    #+#             */
/*   Updated: 2026-07-06 01:47:52 by sabo-gla         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static void	find_earliest_deadline(t_env *env, long long *min_deadline,
		int *burned_dev_id)
{
	int	i;

	i = 0;
	*min_deadline = -1;
	*burned_dev_id = -1;
	while (i < env->config.devs_count)
	{
		if (*min_deadline == -1 || env->dev_list[i].expiry < *min_deadline)
		{
			*min_deadline = env->dev_list[i].expiry;
			*burned_dev_id = env->dev_list[i].index;
		}
		i++;
	}
}

static void	handle_burnout(t_env *env, long long min_deadline,
		int burned_dev_id)
{
	int	i;

	i = 0;
	output_state(env, min_deadline, burned_dev_id, "burned out");
	env->sim_ended = 1;
	while (i < env->config.devs_count)
	{
		pthread_cond_broadcast(&env->usb_list[i].cond);
		i++;
	}
}

void	*monitor_run(void *arg)
{
	t_env			*env;
	long long		min_deadline;
	int				burned_dev_id;
	struct timespec	ts;

	env = (t_env *)arg;
	pthread_mutex_lock(&env->lock_state);
	while (!env->sim_ended)
	{
		find_earliest_deadline(env, &min_deadline, &burned_dev_id);
		if (current_time_ms() >= min_deadline)
		{
			handle_burnout(env, min_deadline, burned_dev_id);
			break ;
		}
		ts.tv_sec = min_deadline / 1000;
		ts.tv_nsec = (min_deadline % 1000) * 1000000;
		pthread_cond_timedwait(&env->cond_monitor, &env->lock_state, &ts);
	}
	pthread_mutex_unlock(&env->lock_state);
	return (NULL);
}
